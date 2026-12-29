package com.bdis.modules.collection.dto;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class HerbBatchImageBindRequest {

    @NotNull private Long imageId;

    private Long identificationResultId;

    private String imageRole;

    private Integer isPrimary;

    private Integer sortOrder;

    @Size(max = 500) private String remark;
}
